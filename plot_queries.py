import sys
import os
import glob

import matplotlib.pyplot as plt

import numpy as np
import pandas as pd


def plot_result(_names, _colors, _cmaps, _markers, _sizes, _legend_colors, _title, _xs, _ys, _items, _output_dir,
                _suffix):
    scatters = []
    scatters_names = []
    markers = []
    for item in _items:
        plt.plot(_xs[item], _ys[item], color='black', linewidth=0.8)

        colors = _colors
        n = len(_xs[item])
        if n > 1:
            step = 1 / (n - 1)
            colors = [0.0]
            for j in range(n - 1):
                colors.append(colors[j] + step)

        scatters.append(
            plt.scatter(_xs[item], _ys[item], c=colors, marker=_markers[item], s=_sizes[item] / 1.5, cmap=_cmaps[item],
                        vmin=-1., vmax=1., alpha=0.7))  # , label = _names[i]))
        markers.append(plt.plot([], _markers[item], markersize=9, c=_legend_colors[item], label=_names[item]))
        scatters_names.append(_names[item])

    plt.ylim(ymin=0)
    plt.xlim(xmin=0)

    plt.title(_title)

    # plt.yscale('log')
    plt.ylabel('Time (μs / occ)')
    plt.xlabel('Size (bps)')

    plt.tight_layout()

    # plt.savefig(_output_dir + '/' + 'COLL-' + _title + '-clean.png')
    # plt.legend(scatters, scatters_names)#, bbox_to_anchor=(1.05, 1), loc=2)
    plt.legend()  # edgecolor = 'inherit')
    plt.savefig(_output_dir + '/' + 'COLL-' + _title + _suffix + '.png')
    plt.show()


if __name__ == "__main__":
    # Count the arguments
    arguments = len(sys.argv) - 1

    if arguments < 4:
        print("The script must be called with: "
              "file of indexes, "
              "file of collections, "
              "directory with query results by collection"
              "output directory")
        exit()

    filename_indexes = sys.argv[1]
    filename_collections = sys.argv[2]
    collection_dir = sys.argv[3]
    output_dir = sys.argv[4]
    global_filename_indexes_to_show = "" if arguments < 5 else sys.argv[5]
    suffix = "" if arguments < 6 else "-" + sys.argv[6]

    print("Indexes:")
    names = {}
    indexes = pd.read_csv(filename_indexes, delimiter=',', encoding='utf-8')
    for i in range(len(indexes.values)):
        names[indexes['name'][i]] = indexes['label'][i]

    print("Collections:")
    collections = pd.read_csv(filename_collections, delimiter=',', encoding='utf-8')
    for c in range(len(collections.values)):
        collection_type = collections['type'][c]
        collection_name = collections['name'][c]
        print('\t' + collection_type + ' - ' + collection_name)

        local_out_dir = output_dir + '/' + collection_type
        if not os.path.exists(local_out_dir):
            os.makedirs(local_out_dir)

        for filepath in sorted(glob.glob(collection_dir + '/' + collection_type + '/' + collection_name + '*.csv')):
            tmp_file = open(local_out_dir + '/' + os.path.basename(filepath) + '.tmp.csv', 'w')

            infile = open(filepath, 'r')
            ln = 0
            for line in infile:
                if ln > 8:
                    tmp_file.write(line)
                ln += 1

            tmp_file.close()

        data_filename = local_out_dir + '/' + collection_name + '-full.csv'

        all_tmp_filenames = [i for i in glob.glob(local_out_dir + '/*.tmp.csv')]
        combined_csv = pd.concat([pd.read_csv(f, delimiter=',', encoding='utf-8') for f in all_tmp_filenames])
        # combined_csv = combined_csv.sort_values(by=["name"], ascending=False)
        combined_csv.to_csv(data_filename, index=False, encoding='utf-8-sig')

        for f in all_tmp_filenames:
            os.remove(f)

        data = pd.read_csv(data_filename, delimiter=',', encoding='utf-8')

        outfile = open(local_out_dir + '/' + collection_name + '-min.csv', 'w')
        outfile.write('label,name,space,time,patterns\n')

        X = []
        Y = []
        for name in indexes.name:
            local_X = []
            local_Y = []

            name_filter = (data.name == name) | data.name.str.contains('^' + name + '/', regex=True)
            for index, row in data[name_filter].iterrows():
                # print(row)
                local_X.insert(0, row["Bits_x_Symbol"])
                local_Y.insert(0, row["Time_x_Occurrence"] * 1000000)

                outfile.write(names[name] + ','
                              + row['name'] + ','
                              + str(local_X[-1]) + ','
                              + str(local_Y[-1]) + ','
                              + str(row["Patterns"]) + '\n')

            X.append(local_X)
            Y.append(local_Y)

        filename_indexes_to_show = global_filename_indexes_to_show if (
                global_filename_indexes_to_show != "") else collection_dir + '/' + collection_type + '/idxs.csv'
        indexes_info = pd.read_csv(filename_indexes_to_show, delimiter=',', encoding='utf-8')

        colors = [0.7]
        plot_result(indexes['label'], colors, indexes['cmap'], indexes['marker'], indexes['marker_size'],
                    indexes['legend_color'], collections['label'][c], X, Y, indexes_info['show'].values,
                    output_dir + '/' + collection_type, suffix)
